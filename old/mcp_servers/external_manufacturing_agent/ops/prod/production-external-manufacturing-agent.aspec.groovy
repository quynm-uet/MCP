DSL_VERSION = 3

import katalka.dsl.azure.Application
import katalka.dsl.azure.TlsCertificateCertManager
import katalka.dsl.azure.SharedEmptyDirVolume

specStorage << [
    subscription: 'toloka-prod',
    kubernetes_context: 'prod-tlk-cluster',
    namespace: 'production-external-manufacturing-agent',
    registry: 'tlkprodregistry.azurecr.io',
    base_host: 'external-manufacturing-agent.workspace-tb-adapter.toloka.dev',
    secret_prefix: 'prod-tlk',
    dns_zone: 'toloka.network'
]

setupNamespace {
    name = specStorage['namespace']
    subscription = specStorage['subscription']
    kubernetesContext = specStorage['kubernetes_context']

    enableServiceMesh = true

    addApplication 'external-manufacturing-agent', {
        setupDeployment {
            replicas = 1
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/toloka-external-manufacturing-agent"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addRoute("${specStorage['base_host']}-api-external-manufacturing-agent", {
                host = specStorage['base_host']
                addPaths('/')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-external-mock-mcp-jwt-secret"
            }
        }
    }
}